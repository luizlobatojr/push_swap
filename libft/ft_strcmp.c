/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ft_strcmp.c                                        :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/06 16:56:05 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/06 16:56:09 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"

int	ft_strcmp(char *s1, char *s2)
{
	int	i;

	i = 0;
	while ((s1[i] != '\0' && s2[i] != '\0'))
	{
		if (s1[i] != s2[i])
		{
			return (s1[i] - s2[i]);
		}
		i++;
	}
	return (s1[i] - s2[i]);
}
/*int main(void)
{
	char src[50] = "Hello World";
	char dest[50] = "Hllo World";
	
	printf("Test:\n");
	printf(" ft_strcmp: %d\n", ft_strcmp(src, dest));
	printf(" strcmp: %d\n", strcmp(src, dest));

    return (0);
    


}*/
