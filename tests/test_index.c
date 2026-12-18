/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   test_index.c                                       :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/17 14:32:56 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/17 18:50:50 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"
#include <stdio.h>

int	main(int argc, char **argv)
{
	t_stack	stack;
	t_node	*current;

	ft_stack_init(&stack);
	if (!ft_parse_args(argc, argv, &stack))
		return (1);
	ft_index_stack(&stack);
	current = stack.top;
	while (current)
	{
		printf("Valor: %d | Índice: %d\n",
			current->value, current->index);
		current = current->next;
	}
	ft_stack_clear(&stack);
	return (0);
}
