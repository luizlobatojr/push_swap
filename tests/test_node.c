/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   test_node.c                                        :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/15 19:51:16 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/16 05:32:45 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"
#include <stdio.h>

int	main(void)
{
	t_node	*node;

	node = ft_node_new(42);
	if (!node)
		return (1);
	printf("Value: %d\n", node->value);
	printf("Index: %d\n", node->index);
	printf("Prev: %p\n", (void *)node->prev);
	printf("Next: %p\n", (void *)node->next);
	free(node);
	return (0);
}
